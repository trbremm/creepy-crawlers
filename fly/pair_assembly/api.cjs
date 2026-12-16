module.exports = () => {
  let initialHeight;
  let previousGap;
  return ({relative, peerHeading, flow, height, dt}) => {
    initialHeight ??= height;
    const [x,y] = relative;
    const gap = Math.hypot(x,y);
    const gapSpeed = (gap - (previousGap ?? gap)) / dt;
    previousGap = gap;
    const radial = Math.max(-0.75, Math.min(0.75, 12 * (gap - 0.095) + 1.2 * gapSpeed));
    const midAngle = Math.atan2(peerHeading[1], peerHeading[0]) / 2;
    const radius = Math.max(0.00001,gap);
    return [
      0.65 * Math.cos(midAngle) + radial*x/radius,
      0.65 * Math.sin(midAngle) + radial*y/radius,
      8 * (initialHeight - height) - 0.5 * flow[2]
    ];
  };
};
