/* Scrub matched Python recordings of the one-joint completion experiment. */
(() => {
  const panel = document.getElementById('bend-completion');
  const canvas = document.getElementById('bend-replay');
  const fixture = document.getElementById('bend-fixture');
  const slider = document.getElementById('bend-time');
  const play = document.getElementById('bend-play');
  const reading = document.getElementById('bend-reading');
  const P = Pyro.kit(canvas.getContext('2d'));
  let data, timer;
  globalThis.addEventListener?.('davinci-redraw', () => paint());
  function paint() {
    if (!data) return;
    const runs = data[fixture.value];
    const frame = Number(slider.value);
    const captions = [];
    P.ground(canvas.width, canvas.height);
    for (const [i, arm] of ['rolling', 'latched'].entries()) {
      const row = runs[arm].trace[frame];
      const center = 180 + i * 360;
      const to = ([x, z]) => [center + 144 * x, 38 + 144 * (2.2 - z)];
      const joints = row.points.map(to);
      const label = i ? 'Held completion' : 'Rolling history';
      const status = row.failed ? 'load stop' : row.enabled ? 'driving' : row.completed ? 'completed' : 'waiting';
      P.label(label, center - 60, 22);
      P.thread([center - 64, 38], [center + 64, 38]);
      if (runs[arm].wall !== null) {
        const [x] = to([runs[arm].wall, 2.2]);
        P.seg(x, 40, x, 282);
      }
      P.tube(joints, joints.map((_, j) => Math.max(2.4, 6 - 0.26 * j)), { wash: row.enabled ? 'ember' : 'ash' });
      P.knot(joints[0][0], joints[0][1], 5);
      P.label(status, center - 38, 289);
      captions.push(`${label} ${status}, bend ${row.travel.toFixed(2)} rad`);
    }
    reading.textContent = `${(frame * 0.04).toFixed(2)} s · ${captions.join(' · ')}`;
  }
  function pause() {
    clearInterval(timer);
    timer = undefined;
    play.textContent = 'Play';
  }
  play.addEventListener('click', () => {
    if (timer) { pause(); return; }
    if (!data) return;
    if (Number(slider.value) === Number(slider.max)) slider.value = 0;
    play.textContent = 'Pause';
    timer = setInterval(() => {
      slider.value = Number(slider.value) + 1;
      paint();
      if (slider.value === slider.max) pause();
    }, 40);
  });
  fixture.addEventListener('change', () => { pause(); slider.value = 0; paint(); });
  slider.addEventListener('input', () => { pause(); paint(); });
  panel.addEventListener('toggle', async () => {
    if (!panel.open) { pause(); return; }
    if (data) return;
    try {
      const response = await fetch('completion.json');
      if (!response.ok) throw new Error(response.statusText);
      data = await response.json();
      slider.max = data.clear.rolling.trace.length - 1;
      paint();
    } catch (error) {
      reading.textContent = 'Recording could not be loaded.';
      console.error(error);
    }
  });
  if (location.hash === '#bend-completion') panel.open = true;
})();
