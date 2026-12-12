'use strict';

module.exports = () => ({cue, hunger, height}) =>
  [0.85 * hunger * cue[0], 0.85 * hunger * cue[1], 4 * (0.20 - height)];
