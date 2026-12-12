const clamp = value => Math.max(-0.65, Math.min(0.65, value));

module.exports = (replaceRejoin, steerRejoin) => {
  let previousGap;
  let gapRate = 0;
  let cruiseHeight;
  return sense => {
    const {relative, peerHeading, height, dt} = sense;
    cruiseHeight ??= height;
    const [x, y] = relative;
    const gap = Math.hypot(x, y);
    const rate = previousGap === undefined ? 0 : (gap - previousGap) / dt;
    previousGap = gap;
    gapRate += dt / (0.025 + dt) * (rate - gapRate);
    const spring = 9 * (gap - 0.095);
    const spacing = replaceRejoin ? Math.min(0, spring) + replaceRejoin(gap) : spring;
    const approach = clamp(spacing + 1.4 * gapRate);
    const divisor = Math.max(1e-8, gap);
    const command = [
      0.27 * (1 + peerHeading[0]) + approach * x / divisor,
      0.27 * peerHeading[1] + approach * y / divisor,
      5 * (cruiseHeight - height),
    ];
    if (steerRejoin) {
      const [u, v] = steerRejoin([x, y], sense);
      // Move only the attraction's marginal contribution through the clamp.
      // The passive spring and damping still act along the present bearing.
      const passive = clamp(Math.min(0, spring) + 1.4 * gapRate);
      const attraction = approach - passive;
      command[0] += attraction * (u - x) / divisor;
      command[1] += attraction * (v - y) / divisor;
    }
    return command;
  };
};
