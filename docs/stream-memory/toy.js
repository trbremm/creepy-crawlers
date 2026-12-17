window.mountToy = ({canvas, pen, data, result}) => {
  const runs = data.filter(run => run.arm === 'overlap');
  const mean = values => values.reduce((a, b) => a + b, 0) / values.length;
  const label = (text, x, y, size = 25) => pen.label(text, x, y, {size, align: 'center'});
  const x = tick => 87 + (tick - 1) * 26;
  return ({streams, delay}) => {
    const rows = runs.map(run => run.rows.find(row => row.streams === streams));
    const total = mean(rows.map(row => row.total));
    const scores = [];
    pen.ground(canvas.width, canvas.height);
    label('Total capacity   ' + total.toFixed(2), 230, 52, 32);
    label('Per stream   ' + (total / streams).toFixed(2), 670, 52, 32);
    pen.nervous([[55, 92], [850, 92]]);
    pen.nervous([[x(delay), 116], [x(delay), 422]], {w: 3});
    for (let i = 0; i < streams; i++) {
      const y = 270 + (i - (streams - 1) / 2) * 52;
      label(i + 1, 39, y);
      pen.line([[70, y], [858, y]], {a: .35});
      for (let tick = 1; tick <= 30; tick++) {
        const score = mean(rows.map(row => row.curves[i][tick - 1]));
        if (tick === delay) {
          scores.push(score);
          pen.circle(x(tick), y, 17);
        }
        pen.ball(x(tick), y, Math.max(1, 12 * Math.sqrt(score)),
                 {wash: Pyro.tint(tick === delay ? 'ember' : 'sea', .55), seed: 31 * i + tick});
      }
    }
    for (const t of [1, 5, 10, 15, 20, 25, 30]) label(t, x(t), 451);
    label('Ticks back', 450, 499, 28);
    result.value = 'At delay ' + delay + ', mean r² is ' + mean(scores).toFixed(3) +
      '. Total capacity is ' + total.toFixed(2) + ', or ' + (total / streams).toFixed(2) + ' per stream.';
  };
};
