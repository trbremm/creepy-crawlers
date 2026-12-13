// Experimenter only. The animal receives the resulting receptor samples.
export function shelterMove(task, tick, state) {
  const [x, y] = state.position;
  if (task === 'short' || task === 'long') {
    if (tick === 100) return [x + 0.3, y];
    if (tick === (task === 'short' ? 136 : 165)) return [0.2, 0.82];
  }
  if (task === 'shuttle') {
    if (state.goal[0] > 2 && x >= 1.9) return [0.25, 0.82];
    if (state.goal[0] < 0.5 && x <= 0.9) return [2.55, 0.82];
  }
}
