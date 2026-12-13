/** Roll to a mark straight ahead and stop on it: two hand rules at the roll port.
 *
 * Scaffolds for bring-up, not a learned part. Both read only what a body card
 * (sphero/bodycard.py) holds, so the same rule can run on the twin's guess, on
 * a fitted card or on the real ball:
 *
 *   $env:BODY_CARD='card.json'; $env:MARK_M='0.4'; $env:RULE='coast'
 *   python sphero/hardware.py controller --arm --gain 200 --address ADDR --seconds 5 --out run.jsonl sphero/roll-to-mark.mjs
 *
 * --gain 200 makes the host's speed x 200 the motor units asked for here.
 */
import { readFileSync } from 'node:fs';
import { makeController, TWIN_GUESS } from '../docs/bolt/body/rules.mjs';

export { makeController, TWIN_GUESS };

export function createController() {
  const card = process.env.BODY_CARD ? JSON.parse(readFileSync(process.env.BODY_CARD, 'utf8')) : TWIN_GUESS;
  return makeController({ rule: process.env.RULE || 'coast', card, mark: Number(process.env.MARK_M || 0.4) });
}
