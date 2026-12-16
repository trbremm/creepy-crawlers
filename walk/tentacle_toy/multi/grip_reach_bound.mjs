/** Generous fixed-contact reach bound for the recorded far-mouth trials. */
import assert from 'node:assert/strict';
import {readFileSync, writeFileSync} from 'node:fs';
import {MOUTH_DEPTH} from '../../../docs/tentacle/spatial.mjs';

const root = [-0.75, 0, 2.2], mouths = {far: [0.35, MOUTH_DEPTH, 0.924], near: [0, MOUTH_DEPTH, 1.33]};
const asset = JSON.parse(readFileSync(new URL('../../../docs/tentacle/tent.json', import.meta.url), 'utf8'));
// makeHoles uses a 1.6 m arm with 16 equally spaced sections.
const xml = asset.xml.musc24_16, length = 1.6 / 16, ballRadius = 0.05, deliveryRadius = 0.2 + ballRadius;
const recordings = JSON.parse(readFileSync(new URL('../../results/tentacle_carry_20261211T083122685Z.json', import.meta.url), 'utf8'));
const rows = [];
for (const [mouth, point] of Object.entries(mouths)) for (const segment of [8, 9, 10]) {
  const match = xml.match(new RegExp(`<geom name="g${segment}"[^>]* size="([^"]+)"`));
  assert(match, `missing segment ${segment}`);
  const radius = Number(match[1]);
  const rootDistance = Math.hypot(...point.map((x, i) => x - root[i]));
  // Even the distal cap may be used. The sum permits arbitrary orientations
  // and separation up to the two radii; it is an upper bound, not a pose.
  const maxRootToBall = (segment + 1) * length + radius + ballRadius;
  const minimumMouthDistance = Math.max(0, rootDistance - maxRootToBall);
  const cases = mouth === 'far' ? recordings.filter(r => r.segment === segment) : [];
  assert(mouth !== 'far' || cases.length === 16);
  rows.push({mouth, segment, rootDistance, maxRootToBall, minimumMouthDistance,
    deliveryRadius, excluded: minimumMouthDistance > deliveryRadius,
    recorded: cases.length, recordedDeliveries: cases.reduce((sum, r) => sum + r.delivered, 0)});
}
const out = {root, mouths, length, ballRadius, assumptions: 'Rigid links; continuous contact of the sphere with this section. Ignores joint limits and obstacles.', rows};
const path = process.argv[2];
if (path) writeFileSync(path, JSON.stringify(out, null, 2) + '\n', {flag:'wx'});
console.table(rows);
