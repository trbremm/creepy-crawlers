/* Two circular layers with a shared local graph. Sensor writes and raw motor
   conversion are the only code outside the trained dynamics. */
(function (root) {
  'use strict';
  const turns = Math.PI * 2;
  const fieldCount = 8;
  const linkCount = 4;

  function localFields(observation, goal, previous, delay) {
    const { pos, th, velocity, yawRate } = observation;
    const x = goal[0] - pos[0], y = goal[1] - pos[1];
    const c = Math.cos(th), s = Math.sin(th);
    return [
      x * c + y * s, -x * s + y * c, Math.hypot(x, y),
      (velocity[0] * c + velocity[1] * s) / 0.45,
      (-velocity[0] * s + velocity[1] * c) / 0.45,
      yawRate / 5, previous[0] / 255, previous[1] / 255,
      delay[0] / 300, delay[1] / 300
    ];
  }

  class MotorVolume {
    constructor(model, { delay = [80, 80], density = 1, jitter = 0 } = {}) {
      this.delay = delay;
      this.centerField = model.centerField;
      this.recurrent = model.recurrent;
      this.useMotorHistory = model.useMotorHistory !== false;
      this.relief = model.relief;
      this.heldRelief = 0;
      this.count = Math.max(4, Math.round(model.anchors * density));
      const { count } = this;
      this.state = new Float64Array(2 * count);
      this.next = new Float64Array(2 * count);
      this.bias = model.bias;
      this.ports = Array.from({ length: 2 * count }, (_, i) => {
        const layer = Math.floor(i / count);
        const sector = i % count;
        const angle = turns * sector / count + jitter * Math.sin(2.31 * (sector + 1));
        const anchor = (angle / turns * model.anchors + model.anchors) % model.anchors;
        const a = Math.floor(anchor), b = (a + 1) % model.anchors, fraction = anchor - a;
        const interpolate = (weights, width) => Array.from({ length: width }, (_, j) => {
          const first = weights[(layer * model.anchors + a) * width + j];
          const second = weights[(layer * model.anchors + b) * width + j];
          return first + fraction * (second - first);
        });
        return {
          c: Math.cos(angle), s: Math.sin(angle), leak: layer === 0 ? 0.7 : 0.18,
          field: interpolate(model.field, fieldCount), links: interpolate(model.links, linkCount),
          motor: interpolate(model.motor, 2),
          prev: layer * count + (sector + count - 1) % count,
          next: layer * count + (sector + 1) % count,
          other: (1 - layer) * count + sector
        };
      });
    }

    step(observation, goal, previous, socketField) {
      const f = localFields(observation, goal, previous, this.delay);
      if (this.centerField) {
        const { sensitivity, reach } = this.centerField;
        const gain = 1 + (sensitivity - 1) / (1 + (f[2] / reach) ** 2);
        for (let i = 0; i < 3; i++) f[i] *= gain;
      }
      if (socketField) f[2] = socketField.range;
      const h = this.state, next = this.next;
      let left = 0, right = 0;
      for (let i = 0; i < next.length; i++) {
        const p = this.ports[i], w = p.field, r = p.links;
        const goalArrow = socketField ? socketField.arrow[i] : f[0] * p.c + f[1] * p.s;
        const velocityArrow = f[3] * p.c + f[4] * p.s;
        const motorArrow = this.useMotorHistory ? f[6] * p.c + f[7] * p.s : 0;
        let drive = w[0] * goalArrow + w[1] * velocityArrow + w[2] * f[2] +
          w[3] * f[5] + w[4] * motorArrow + w[5] * f[8] + w[6] * f[9] + w[7];
        if (this.recurrent) {
          drive += r[0] * h[i] + (r[1] * h[p.prev] + r[2] * h[p.next] + r[3] * h[p.other]) / 3;
          next[i] = (1 - p.leak) * h[i] + p.leak * Math.tanh(drive);
        } else {
          next[i] = Math.tanh(drive);
        }
        left += next[i] * p.motor[0];
        right += next[i] * p.motor[1];
      }
      this.state = next;
      this.next = h;
      let gain = 1;
      if (this.relief) {
        const { velocity, yawRate } = observation;
        const cues = [f[2], Math.hypot(...velocity), Math.abs(yawRate)];
        const quiet = this.relief.channels.reduce((product, [bias, weight], i) =>
          product / (1 + Math.exp(-(bias + weight * cues[i]))), 1);
        this.heldRelief += this.relief.rate * (quiet - this.heldRelief);
        // A fresh movement cue opens the motor port even while old relief decays.
        gain = 1 - quiet * this.heldRelief;
      }
      return [
        Math.round(255 * gain * Math.tanh(left / this.count + this.bias[0])),
        Math.round(255 * gain * Math.tanh(right / this.count + this.bias[1]))
      ];
    }
  }

  const api = { MotorVolume, localFields };
  if (typeof module !== 'undefined') module.exports = api;
  else root.BoltMotorVolume = api;
})(typeof window !== 'undefined' ? window : globalThis);
