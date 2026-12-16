// Store world-frame angles so observer yaw does not look like peer motion.
const HORIZON_MS = 40;
const HISTORY_MS = 20;

const angleBetween = (a, b) => Math.atan2(Math.sin(b - a), Math.cos(b - a));

function makeBearingLead(dt) {
  const ticks = Math.round(HISTORY_MS / 1000 / dt);
  const history = new Array(ticks + 1);
  let index = 0;
  return ([x, y], {yaw}) => {
    const previous = history[(index + ticks) % history.length];
    const older = history[index];
    const bearing = Math.hypot(x, y) > 1e-8 ? yaw + Math.atan2(y, x) : undefined;
    history[index] = bearing;
    index = (index + 1) % history.length;
    if (bearing === undefined || previous === undefined || older === undefined) return [x, y];
    const lead = (HORIZON_MS / 1000) * angleBetween(older, previous) / (ticks * dt);
    const c = Math.cos(lead), s = Math.sin(lead);
    return [c * x - s * y, s * x + c * y];
  };
}

module.exports = {HORIZON_MS, HISTORY_MS, angleBetween, makeBearingLead};
