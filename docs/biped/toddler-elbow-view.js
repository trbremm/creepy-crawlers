{
  const section = document.querySelector('#toddler-elbow');
  const canvas = section.querySelector('canvas');
  const slider = section.querySelector('input');
  const readout = section.querySelector('output');
  const selector = section.querySelector('select');
  const legend = section.querySelector('[data-legend]');

  Promise.all(['toddler-elbow-replay.json', 'toddler-elbow-resistance-replay.json'].map(url =>
    fetch(url).then(response => {
      if (!response.ok) throw new Error('Replay unavailable');
      return response.json();
    })
  )).then(([growth, resistance]) => {
    const ctx = canvas.getContext('2d');
    const pyro = Pyro.kit(ctx);

    function render() {
      const isGrowth = selector.value === 'growth';
      const rows = isGrowth ? growth : resistance;
      const { width, height } = canvas.getBoundingClientRect();
      if (!width || !height) return;
      const scale = window.devicePixelRatio || 1;
      canvas.width = Math.round(width * scale);
      canvas.height = Math.round(height * scale);
      ctx.setTransform(scale, 0, 0, scale, 0, 0);
      pyro.ground(width, height);

      const finalTime = rows.at(-1)[0];
      const maximumError = Math.ceil(10 * Math.max(...rows.flatMap(row => row.slice(2)))) / 10;
      const x = time => 43 + time / finalTime * (width - 63);
      const y = error => height - 31 - error / maximumError * (height - 56);
      pyro.wash(g => g.rect(x(3), y(maximumError), x(7) - x(3), y(0) - y(maximumError)), 'ash', .09);
      pyro.seg(x(0), y(0), x(finalTime), y(0), { ends: false });
      pyro.seg(x(0), y(0), x(0), y(maximumError), { ends: false });
      pyro.label('Angle error', 9, 17);
      pyro.label(String(maximumError), 9, y(maximumError) + 10);
      pyro.label('0 rad', 9, y(0) + 3);
      pyro.label('0 s', x(0), height - 9);
      pyro.label('10 s', x(finalTime), height - 9, { align: 'right' });

      for (const [column, tint, lineWidth] of [[2, 'ash', 2], [3, 'ember', 1.6], [4, 'moss', 1.2]]) {
        pyro.line(rows.map(row => [x(row[0]), y(row[column])]),
          { col: Pyro.tint(tint, .94), w: lineWidth, wob: 0, ends: false });
      }

      const [time, perturbation, unchanged, orange, green] = rows[Number(slider.value)];
      pyro.seg(x(time), y(0), x(time), y(maximumError), { a: .6, ends: false, wob: 0 });
      slider.setAttribute('aria-valuetext', `${time.toFixed(2)} seconds`);
      const disturbance = isGrowth ? `mass ${perturbation.toFixed(2)}×` : `external torque ${perturbation.toFixed(3)} N m`;
      const labels = isGrowth ? ['fixed calibration', 'live calibration'] : ['load to fit only', 'load to fit and motion'];
      legend.textContent = `Blue shows the unchanged reference, orange ${labels[0]}, and green ${labels[1]}.`;
      readout.textContent = `${time.toFixed(2)} s · ${disturbance} · unchanged ${unchanged.toFixed(3)} rad · ${labels[0]} ${orange.toFixed(3)} rad · ${labels[1]} ${green.toFixed(3)} rad`;
    }

    slider.max = growth.length - 1;
    slider.value = growth.length - 1;
    slider.disabled = false;
    selector.disabled = false;
    selector.addEventListener('change', render);
    slider.addEventListener('input', render);
    new ResizeObserver(render).observe(canvas.parentElement);
    render();
  }).catch(() => {
    readout.textContent = 'The recorded replay could not be loaded.';
  });
}
