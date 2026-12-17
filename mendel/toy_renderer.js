// Generated from a Mendel display genome. The page carries only the plotted values.
window.mountToy = ({canvas, pen, data, result}) => {
  let mark = "__MARK__";
  const {xs, axis, labels, series} = data;
  const text = (s, x, y, size = 23, align = 'center') =>
    pen.label(String(s), x, y, {size, align, base: 'middle'});
  const fmt = n => Number(n.toPrecision(4)).toString();
  const x = i => 202 + i * 634 / (xs.length - 1);
  // A local gene flip changes the drawing alone. Download the same format Mendel reads.
  const panel = document.createElement('details');
  panel.className = 'cc-more-text';
  panel.innerHTML = '<summary>Try a drawing gene</summary>' +
    '<p>Swap stems for beads and check the mean. Save a copy to keep your choice.</p>' +
    '<div class="cc-row"><button type="button" class="cc-btn"></button>' +
    '<a download="toy.genome.json">Save genome</a></div>';
  document.getElementById('controls').after(panel);
  const flip = panel.querySelector('button');
  let current;
  function refresh() {
    flip.textContent = mark === 'stems' ? 'Show beads' : 'Show stems';
    const genome = JSON.stringify({...data.genome, mark}, null, 2) + '\n';
    panel.querySelector('a').href = 'data:application/json;charset=utf-8,' + encodeURIComponent(genome);
  }
  flip.onclick = () => {
    mark = mark === 'stems' ? 'beads' : 'stems';
    refresh();
    render(current);
  };
  refresh();
  function render(state) {
    current = state;
    const {column, group = 0, metric = 0} = state;
    const focus = column - 1;
    const {name, grid} = series[metric];
    const points = grid.flat().filter(Boolean).flatMap(cell => cell.values);
    const low = Math.min(0, ...points), high = Math.max(0, ...points);
    const height = 362 / labels.length;
    const cell = grid[group][focus];
    const reading = cell ? 'mean ' + fmt(cell.mean) + ' (' + cell.values.length + ' rows)' : 'no reading';
    pen.ground(canvas.width, canvas.height);
    text(name, 37, 43, 32, 'left');
    text(axis + ' ' + fmt(xs[focus]) + ' · ' + (cell ? fmt(cell.mean) : 'gap'), 860, 43, 30, 'right');
    pen.nervous([[36, 82], [864, 82]]);
    pen.nervous([[x(focus), 94], [x(focus), 462]], {w: 2, a: .6});
    grid.forEach((line, j) => {
      const bottom = 93 + height * (j + 1);
      const y = n => bottom - 11 - (n - low) / (high - low) * (height - 24);
      const active = j === group;
      text(labels[j].replaceAll('_', ' '), 153, bottom - height / 2,
           Math.min(active ? 26 : 22, 240 / labels[j].length), 'right');
      pen.line([[178, y(0)], [860, y(0)]], {a: .45});
      line.forEach((item, i) => {
        if (!item) return;
        const selected = active && i === focus;
        const cx = x(i), cy = y(item.mean);
        if (mark === 'stems') {
          pen.nervous([[cx, y(0)], [cx, cy]], {w: active ? 4 : 2});
          pen.ball(cx, cy, active ? 9 : 6, {wash: Pyro.tint(selected ? 'ember' : 'sea', .65)});
        } else {
          item.values.forEach((v, k) => {
            const offset = ((k + .5) / item.values.length - .5) * 32;
            pen.ball(cx + offset, y(v), active ? 5 : 3, {wash: Pyro.tint(selected ? 'ember' : 'sea', .65)});
          });
          pen.circle(cx, cy, 10);
        }
        if (selected) pen.circle(cx, cy, 16, {w: 2.5});
      });
    });
    xs.forEach((v, i) => {
      if (xs.length <= 8 || i === focus || i % 2 === 0) text(fmt(v), x(i), 482, 22);
    });
    text(axis, 510, 518, 23);
    result.value = (labels.length > 1 ? 'Group “' + labels[group].replaceAll('_', ' ') + '” · ' : '') + axis + ' ' + xs[focus] + ' · ' + name + ' · ' + reading;
  }
  return render;
};
