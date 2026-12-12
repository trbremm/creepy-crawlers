export const targetTolerance=0.018;

export function forwardProjection(pose, goal, range = Math.hypot(goal[0] - pose.pos[0], goal[1] - pose.pos[1])) {
  if (range === 0) return 0;
  const dx = goal[0] - pose.pos[0], dy = goal[1] - pose.pos[1];
  return (dx * Math.cos(pose.th) + dy * Math.sin(pose.th)) / range;
}
