{
  const canvas = document.getElementById('turn-view');
  const swivel = document.getElementById('head-swivel');
  const mirror = document.getElementById('turn-mirror');
  const swivelValue = document.getElementById('swivel-value');
  const readings = document.getElementById('turn-readings');
  const draw = Pyro.kit(canvas.getContext('2d'));
  const radians = Math.PI / 180;

  function render() {
    const side = mirror.checked ? -1 : 1;
    const head = side * Number(swivel.value);
    const pelvisBearing = side * 8;
    const headBearing = pelvisBearing - head;
    const describe = degrees => degrees === 0 ? '0°' :
      `${Math.abs(degrees)}° ${degrees > 0 ? 'left' : 'right'}`;
    swivelValue.textContent = describe(head);
    readings.textContent = `Head cue ${describe(headBearing)}. Pelvis cue ${describe(pelvisBearing)}.`;

    // Both arrows use the same forward reference to show the change in sign.
    const width = canvas.clientWidth;
    const height = canvas.clientHeight;
    if (!width || !height) return;
    canvas.width = width;
    canvas.height = height;
    draw.ground(width, height);
    const center = width * 0.48;
    const length = Math.min(width * 0.34, height * 0.46);
    for (const [label, angle, row] of [
      ['Head', headBearing, height * 0.3],
      ['Pelvis', pelvisBearing, height * 0.73],
    ]) {
      draw.label(label, width * 0.07, row + 4);
      draw.thread(center, row, center + length, row);
      draw.arrow(center, row, center + length * Math.cos(angle * radians),
        row - length * Math.sin(angle * radians));
      draw.knot(center, row, 3);
    }
  }

  swivel.addEventListener('input', render);
  mirror.addEventListener('change', render);
  new ResizeObserver(render).observe(canvas);
  render();
}
