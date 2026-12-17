(() => {
  'use strict';
  const { runSensorTrial, dt } = globalThis.BoltSensors;
  const byId = id => document.getElementById(id);
  const fixture = byId('fixture');
  const noise = byId('noise');
  const truth = byId('truth');
  const slider = byId('time');
  const chart = byId('chart');
  const ctx = chart.getContext('2d');
  const play = byId('play');
  const magnitude = v => Math.hypot(v[0], v[1]);
  const distance = value => (100 * value).toFixed(1) + ' cm';
  const pair = (a, b, unit) => a.toFixed(2) + ' right, ' + b.toFixed(2) + ' forward ' + unit;
  const channels = {
    gyro: ['Gyroscope', value => [value.pitch, value.roll, value.yaw].map(v => v.toFixed(1)).join(' / ') + ' °/s (pitch / roll / yaw)'],
    accelerometer: ['Accelerometer', value => pair(value.x, value.y, 'g') + ', ' + value.z.toFixed(2) + ' up g'],
    encoder: ['Motor encoders', value => pair(value.x, value.y, 'cm/s')],
    light: ['Ambient light', value => value.lux.toFixed(0) + ' lux'],
    compass: ['Compass', value => value.heading.toFixed(1) + '°'],
  };
  let run, frameId = null, playbackStart;

  function drawChart(age) {
    ctx.fillStyle = '#f2e7d2';
    ctx.fillRect(0, 0, chart.width, chart.height);
    const upper = 58, lower = chart.height - 30, left = 48, right = chart.width - 22;
    const plotX = tick => left + tick / (run.frames.length - 1) * (right - left);
    const origin = run.truth[0].position;
    const actual = run.truth.map(({ position }) => magnitude(position.map((p, i) => p - origin[i])));
    const worldMax = truth.checked ? Math.max(...actual) : 0;
    const scale = Math.max(0.1, worldMax, ...run.frames.map(f => f.aligned ?
      Math.max(magnitude(f.aligned.encoder), magnitude(f.aligned.inertial)) : 0));
    const y = metres => lower - metres / scale * (lower - upper);

    ctx.strokeStyle = '#b29e81';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(left, upper);
    ctx.lineTo(left, lower);
    ctx.lineTo(right, lower);
    ctx.stroke();
    ctx.fillStyle = '#34251c';
    ctx.font = '14px sans-serif';
    ctx.fillText(distance(scale), 5, upper);
    ctx.fillText('0', 26, lower);
    ctx.fillText('0 s', left, lower + 18);
    ctx.fillText(run.frames.at(-1).t.toFixed(1) + ' s', right - 29, lower + 18);

    function trace(color, title, offset, points) {
      ctx.strokeStyle = color;
      ctx.fillStyle = color;
      ctx.fillText(title, offset, 26);
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      points.forEach(([tick, length], i) => {
        if (i === 0) ctx.moveTo(plotX(tick), y(length));
        else ctx.lineTo(plotX(tick), y(length));
      });
      ctx.stroke();
      if (points.length) {
        const [tick, length] = points.at(-1);
        ctx.beginPath();
        ctx.arc(plotX(tick), y(length), 4, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    const received = run.frames.slice(0, age + 1).map(frame => frame.aligned).filter(Boolean);
    trace('#965625', 'Encoders', 48, received.map(row => [row.tick, magnitude(row.encoder)]));
    trace('#236675', 'Accelerometer + gyro', 167, received.map(row => [row.tick, magnitude(row.inertial)]));
    if (truth.checked) {
      const last = received.at(-1)?.tick ?? 0;
      ctx.setLineDash([5, 5]);
      trace('#50413a', 'Ground truth', 366, actual.slice(0, last + 1).map((value, tick) => [tick, value]));
      ctx.setLineDash([]);
    }
  }

  window.addEventListener('davinci-redraw', () => draw());
  function draw() {
    const age = Number(slider.value);
    const frame = run.frames[age];
    byId('time-readout').textContent = frame.t.toFixed(2) + ' s';
    byId('packets').replaceChildren(...Object.entries(channels).map(([key, [title, format]]) => {
      const row = document.createElement('tr');
      const sample = frame.latest[key];
      const ageMs = sample ? Math.round((frame.t - sample.sampledAt) * 1000) + ' ms' : '—';
      for (const value of [title, sample ? format(sample.values) : 'Awaiting first packet', ageMs]) {
        const cell = document.createElement('td');
        cell.textContent = value;
        row.append(cell);
      }
      return row;
    }));
    const aligned = frame.aligned;
    byId('comparison').textContent = aligned
      ? 'Same sample time (' + (aligned.tick * dt).toFixed(2) + ' s) · Encoder distance ' +
        distance(magnitude(aligned.encoder)) + ' · Inertial distance ' +
        distance(magnitude(aligned.inertial)) + ' · Disagreement ' + distance(aligned.disagreement) +
        ' · Gyro-based heading ' + aligned.heading.toFixed(1) + '°' +
        (run.fixture === 'tilt' ? ' · Accelerometer assuming level reports ' + distance(magnitude(aligned.levelAssumed)) : '')
      : 'Waiting for encoder and inertial readings from the same time.';
    drawChart(age);
  }

  function pause() {
    if (frameId !== null) cancelAnimationFrame(frameId);
    frameId = null;
    play.textContent = 'Play';
  }

  function tick(now) {
    if (playbackStart === undefined) playbackStart = now - Number(slider.value) * dt * 1000;
    slider.value = Math.min(run.frames.length - 1, Math.floor((now - playbackStart) / (dt * 1000)));
    draw();
    if (Number(slider.value) >= run.frames.length - 1) pause();
    else frameId = requestAnimationFrame(tick);
  }

  function prepare() {
    pause();
    run = runSensorTrial({ fixture: fixture.value, noisy: noise.checked });
    slider.value = run.frames.length - 1;
    draw();
  }

  play.addEventListener('click', () => {
    if (frameId !== null) {
      pause();
      return;
    }
    if (Number(slider.value) >= run.frames.length - 1) slider.value = 0;
    playbackStart = undefined;
    play.textContent = 'Pause';
    frameId = requestAnimationFrame(tick);
  });
  fixture.addEventListener('change', prepare);
  noise.addEventListener('change', prepare);
  truth.addEventListener('change', draw);
  slider.addEventListener('input', () => { pause(); draw(); });
  prepare();
})();
