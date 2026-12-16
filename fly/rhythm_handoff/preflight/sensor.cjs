'use strict';

module.exports = ({makeCadence}) => {
  const cadence = makeCadence();
  let previous = null;
  let bearing = [0, 0];
  return (ring, dt) => {
    const change = previous ? ring.map((level, i) => level - previous[i]) : [];
    previous = ring;
    const pulse = change.reduce((sum, level) => sum + level, 0) > 0.12;
    if (pulse) {
      const arrow = change.reduce(([x, y], level, i) => {
        const angle = 2 * Math.PI * i / ring.length;
        return [x + level * Math.cos(angle), y + level * Math.sin(angle)];
      }, [0, 0]);
      const length = Math.hypot(...arrow);
      if (length > 0.06) bearing = arrow.map(value => value / length);
    }
    const evidence = cadence({pulse, dt});
    return bearing.map(value => value * evidence);
  };
};
