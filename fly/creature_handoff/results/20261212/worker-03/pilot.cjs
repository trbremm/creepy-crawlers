'use strict';
module.exports = () => {
  const clip = a => Math.max(-1, Math.min(1, a));
  let x = 0, y = 0, integral = 0;
  return ({cue, hunger, height, flow, dt}) => {
    const error = 0.20 - height;
    integral = clip(integral + error * dt);
    const climb = clip(12 * error + 5 * integral);
    if (hunger && Math.hypot(...cue) > 0.5) {
      x = y = 0;
      // Allow full forward drive while limiting the coupled yaw response.
      return [cue[0], 0.85 * cue[1], climb];
    }
    // Approximate displacement from the most recent hover anchor.
    x += flow[0] * dt;
    y += flow[1] * dt;
    return [clip(-10 * x - flow[0]), clip(-10 * y - flow[1]), climb];
  };
};

