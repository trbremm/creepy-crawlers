// Keep the founder latch and its absolute switching thresholds unchanged.
import {develop as seams} from './seams.mjs';

export function develop(board, saved) {
  if (saved) return seams(board, saved);
  const newborn = seams(board).save();
  newborn.seams.sign = board.polarity.initial.slice();
  return seams(board, newborn);
}
