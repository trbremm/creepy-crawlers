module.exports = (replaceRejoin) => {
  let previousGap;
  let gapRate = 0;
  let cruiseHeight;
  return ({relative, peerHeading, height, dt}) => {
    cruiseHeight ??= height;
    const [x, y] = relative;
    const gap = Math.hypot(x, y);
    const rate = previousGap === undefined ? 0 : (gap - previousGap) / dt;
    previousGap = gap;
    gapRate += dt / (0.025 + dt) * (rate - gapRate);
    const spring = 9 * (gap - 0.095);
    const spacing = replaceRejoin ? Math.min(0, spring) + replaceRejoin(gap) : spring;
    const approach = Math.max(-0.65, Math.min(0.65, spacing + 1.4 * gapRate));
    const divisor = Math.max(1e-8, gap);
    return [
      0.27 * (1 + peerHeading[0]) + approach * x / divisor,
      0.27 * peerHeading[1] + approach * y / divisor,
      5 * (cruiseHeight - height),
    ];
  };
};
