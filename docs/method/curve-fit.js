(async () => {
  const panel = document.querySelector('#curve-fit');
  const canvas = panel.querySelector('canvas');
  const [basis, fixture] = panel.querySelectorAll('select');
  const checkpoint = panel.querySelector('input');
  const reading = panel.querySelector('output');
  const ctx = canvas.getContext('2d');
  const plot = Pyro.kit(ctx);
  const width = canvas.width, height = canvas.height;
  const colors = {
    truth: Pyro.tint('ash', 0.9),
    fixed: Pyro.ink(0.9),
    fading: Pyro.tint('rust', 1),
  };
  const ordinary = (coefficients, x) =>
    coefficients.reduce((y, c, i) => y + c * x ** i, 0);
  const fitted = ([a, b, c = 0], x) => a + b * x + 2 * c * (x * x - 15 / 32);

  try {
    const response = await fetch('curve-fit.json');
    if (!response.ok) throw new Error(response.statusText);
    const cases = await response.json();

    globalThis.addEventListener?.('davinci-redraw', () => draw());
    function draw() {
      const fixtureData = cases[`${basis.value}:${fixture.value}`];
      const index = Number(checkpoint.value);
      const count = 32 + 8 * index;
      const {samples, fixed, fading, initial, changed} = fixtureData;
      const range = Math.max(1, ...samples.map(([, y]) => Math.abs(y))) + 0.2;
      const px = x => 40 + (x + 1) * (width - 72) / 2;
      const py = y => height / 2 - y * (height / 2 - 30) / range;
      plot.ground(width, height);
      for (const x of [-1, -0.5, 0, 0.5, 1]) {
        plot.seg(px(x), 18, px(x), height - 23, {a: 0.17, ends: false});
        plot.label(String(x), px(x), height - 6, {align: 'center'});
      }
      plot.seg(px(-1), py(0), px(1), py(0), {a: 0.35, ends: false});
      plot.label('x', width - 18, height - 6);
      plot.label('y', 12, 21);

      const curves = [
        ['truth', x => ordinary(count === 32 ? initial : changed, x)],
        ['fixed', x => fitted(fixed[index].coefficients, x)],
        ['fading', x => fitted(fading[index].coefficients, x)],
      ];
      for (const [name, predict] of curves) {
        const points = Array.from({length: 81}, (_, i) => {
          const x = i / 40 - 1;
          return [px(x), py(predict(x))];
        });
        if (name === 'truth') {
          for (let i = 0; i + 3 < points.length; i += 5) {
            plot.line(points.slice(i, i + 4), {col: colors[name], w: 1.8, wob: 0.15, ends: false});
          }
        } else {
          plot.line(points, {col: colors[name], w: 2, wob: 0.15, ends: false});
        }
      }
      samples.slice(0, count).forEach(([x, y], i) => {
        plot.circle(px(x), py(y), i < 32 ? 1.8 : 2.8, {a: i < 32 ? 0.38 : 0.76, wob: 0.2});
      });
      const phase = fixture.value === 'switch' && count > 32 ? ` · ${count - 32} since change` : '';
      reading.textContent = `${count} samples${phase} · held-out error ${fixed[index].rmse.toFixed(3)} fixed, ${fading[index].rmse.toFixed(3)} fading`;
    }

    for (const control of [basis, fixture, checkpoint]) {
      control.disabled = false;
      control.addEventListener('input', draw);
    }
    draw();
  } catch (error) {
    reading.textContent = 'The recorded replay could not load.';
    console.error(error);
  }
})();
