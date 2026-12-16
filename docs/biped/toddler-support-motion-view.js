{
  const section = document.querySelector('#toddler-transfer');
  const canvas = section.querySelector('canvas');
  const slider = section.querySelector('input');
  const side = section.querySelector('select');
  const trial = section.querySelector('#toddler-transfer-trial');
  const readout = section.querySelector('output');
  const description = section.querySelector('[data-trial-description]');
  const sideLabel = section.querySelector('[data-side-label]');

  Promise.all(['toddler-support-motion-replay.json', 'toddler-brace-replay.json'].map(url =>
    fetch(url).then(response => {
      if (!response.ok) throw new Error('Replay unavailable');
      return response.json();
    })
  )).then(([{ points, runs }, brace]) => {
    const ctx = canvas.getContext('2d');
    const pyro = Pyro.kit(ctx);
    const names = new Map(points.map((name, index) => [name, index]));
    const chains = [
      ['right_thigh', 'right_shin', 'right_foot', 'right_toe'],
      ['right_upper_arm', 'right_forearm', 'right_hand', 'right_fingertips'],
      ['pelvis', 'abdomen', 'chest', 'neck_base'],
      ['left_thigh', 'left_shin', 'left_foot', 'left_toe'],
      ['left_upper_arm', 'left_forearm', 'left_hand', 'left_fingertips'],
    ];
    const planar = ([x, y, z]) => [x + .42 * y, .24 * y - z];
    const projected = Object.values(runs).flatMap(rows => rows.flatMap(row => row[1].map(planar)));
    const xMin = Math.min(...projected.map(point => point[0]));
    const xMax = Math.max(...projected.map(point => point[0]));
    const yMin = Math.min(...projected.map(point => point[1]));
    const yMax = Math.max(...projected.map(point => point[1]));

    function renderMovement(width, height) {
      const unit = Math.min(width * .86 / (xMax - xMin), height * .77 / (yMax - yMin));
      const project = position => {
        const [x, y] = planar(position);
        return [width / 2 + unit * (x - (xMin + xMax) / 2),
          height / 2 + unit * (y - (yMin + yMax) / 2)];
      };
      const [time, pose, pressure] = runs[side.value][Number(slider.value)];
      const landmark = name => project(pose[names.get(name)]);
      for (const y of [-.24, -.12, 0, .12, .24]) {
        pyro.thread(project([-.2, y, 0]), project([.5, y, 0]), { a: .28 });
      }
      for (const [index, name] of ['right_fingertips', 'left_fingertips', 'right_shin', 'left_shin'].entries()) {
        const [x, y] = landmark(name);
        const size = 1 + pressure[index] * 34;
        pyro.smudge(x, y + 3, size, size * .29);
      }
      for (const [index, chain] of chains.entries()) {
        pyro.tube(chain.map(landmark), Math.max(2, unit * (index === 2 ? .043 : .013)), {
          seed: index + 10, a: index < 2 ? .60 : .90,
        });
      }
      const [headX, headY] = landmark('head');
      pyro.ball(headX, headY, unit * .052, { seed: 8 });

      const [rightPalm, leftPalm, rightRear, leftRear] = pressure.map(load => `${(100 * load).toFixed(1)}%`);
      slider.setAttribute('aria-valuetext', `${time.toFixed(2)} seconds`);
      readout.textContent = `${time.toFixed(2)} s · hands right ${rightPalm}, left ${leftPalm} · rear right ${rightRear}, left ${leftRear} of body weight`;
      description.textContent = 'Coordinated spine, shoulder and elbow targets moved weight to the opposite hand. All six mirrored starts returned to four-point support. The moving hand stayed on the floor.';
    }

    function renderBrace(width, height) {
      const rows = brace[side.value];
      const x = time => 28 + time / 1.5 * (width - 47);
      const y = displacement => height / 2 - displacement / 5 * (height / 2 - 25);
      pyro.wash(g => g.rect(x(.5), y(5), x(.6) - x(.5), y(-5) - y(5)), 'ash', .12);
      pyro.seg(x(0), y(0), x(1.5), y(0), { ends: false });
      pyro.label('Pelvis shift (mm)', 8, 15);
      for (const [label, value] of [['+5', 5], ['0', 0], ['−5', -5]]) {
        pyro.label(label, 6, y(value) + 4);
      }
      pyro.label('0 s', x(0), height - 7);
      pyro.label('1.5 s', x(1.5), height - 7, { align: 'right' });
      for (const [index, color] of ['ember', 'ash', 'plum', 'moss'].entries()) {
        pyro.line(rows.map(row => [x(row[0]), y(row[index + 1])]),
          { col: Pyro.tint(color, .95), w: 1.6, ends: false, wob: 0 });
      }
      const [time, off, exact, lagged, shelf] = rows[Number(slider.value)];
      pyro.seg(x(time), y(-5), x(time), y(5), { a: .6, ends: false, wob: 0 });
      slider.setAttribute('aria-valuetext', `${time.toFixed(2)} seconds`);
      readout.textContent = `${time.toFixed(2)} s · cue off ${off.toFixed(2)} mm · exact ${exact.toFixed(2)} mm · delayed exact ${lagged.toFixed(2)} mm · frozen field ${shelf.toFixed(2)} mm`;
      description.textContent = 'At a small shove, the frozen pressure join cut peak displacement by 24%. Orange is cue off, blue exact, purple delayed exact, and green the frozen field. The roll gain, servo and preload were fixed.';
    }

    function render() {
      const { width, height } = canvas.getBoundingClientRect();
      if (!width || !height) return;
      const density = window.devicePixelRatio || 1;
      canvas.width = Math.round(width * density);
      canvas.height = Math.round(height * density);
      ctx.setTransform(density, 0, 0, density, 0, 0);
      pyro.ground(width, height);
      if (trial.value === 'brace') renderBrace(width, height);
      else renderMovement(width, height);
    }

    slider.max = runs.left.length - 1;
    slider.value = Math.round((runs.left.length - 1) / 3);
    slider.disabled = false;
    side.disabled = false;
    trial.disabled = false;
    trial.addEventListener('change', () => {
      const rows = trial.value === 'brace' ? brace[side.value] : runs[side.value];
      sideLabel.textContent = trial.value === 'brace' ? 'Shove direction' : 'Hand to unload';
      slider.max = rows.length - 1;
      slider.value = Math.round((rows.length - 1) / 3);
      render();
    });
    slider.addEventListener('input', render);
    side.addEventListener('change', render);
    new ResizeObserver(render).observe(canvas.parentElement);
    render();
  }).catch(() => {
    readout.textContent = 'The recorded support motion could not be loaded.';
  });
}
