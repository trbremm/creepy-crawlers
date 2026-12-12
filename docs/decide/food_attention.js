// Test scene only. FoodAttention gets the ordinary retinal columns, never positions.
function setupFork(world, day) {
  const axis = (day - 1) * Math.PI * (3 - Math.sqrt(5));
  const offset = 65 * Math.PI / 180;
  const point = (angle, distance) => [distance * Math.cos(angle), distance * Math.sin(angle)];
  world.p = [0, 0];
  world.th = axis;
  world.food = [-1, 1].map(side => point(axis + side * offset, 2));
  world.sp = point(axis + Math.PI, 7);
}

class FoodAttention {
  constructor(mode) {
    this.mode = mode;
    this.angle = this.level = 0;
    this.heard = this.locked = false;
    if (mode === 'full') return;
    this.state = TreeCore.blank();
    this.ctl = newAttention();
    this.ctl.instant = mode === 'instant';
    // Coprime with 128. Visit separated windows before revisiting their neighbours.
    this.ctl.stride = 49;
  }

  step(fe, heading, dark) {
    const floor = 0.05, tau = 2 * Math.PI, n = fe.length;
    const empty = () => new Array(n).fill(floor);
    if (this.mode === 'full') return dark ? empty() : fe;

    const leaf = sampleLeaf(this.state, this.ctl);
    this.angle = tau * leaf / 128;
    const glimpse = dark || leaf < 0 ? empty() : fe.map((light, i) =>
      Math.cos(heading + tau * i / n - this.angle) >= Math.cos(Math.PI / 6) - 1e-12 ? light : floor);
    this.heard = Math.max(...glimpse) > 0.15;
    respond(this.ctl, this.heard);
    this.level = this.ctl.level;
    this.locked = !this.ctl.speed;
    if (!this.locked) {
      this.last = null;
      return empty();
    }
    // Experimental control keeps the phase but blanks the food eye on a miss.
    if (this.mode === 'phase') return this.heard ? glimpse : empty();
    if (this.heard) this.last = {glimpse, heading};
    if (!this.last) return empty();
    // The relay gates a handwritten snapshot. Compensate for yaw only.
    const shift = Math.round((heading - this.last.heading) * n / tau);
    return this.last.glimpse.map((_, i, a) => a[((i + shift) % n + n) % n]);
  }
}
