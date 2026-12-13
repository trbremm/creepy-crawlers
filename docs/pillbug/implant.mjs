import { Brain, Needs, Memory, onset } from './echo-donor.mjs';

// Four staggered copies sample the latest four ticks. At each tick one
// copy has just advanced, so its older bins cover ages 48..199 inclusive.
export function extendedMemory(seed) {
  const fast = new Memory(seed);
  const slow = Array.from({length: 4}, () => new Memory(seed));
  let phase = 0, bits = 0;
  return { step(pulse) {
    bits = ((bits << 1) | Number(pulse)) & 15;
    const [recent, older] = fast.step(pulse);
    const [, distant] = slow[phase].step(bits !== 0);
    phase = (phase + 1) % slow.length;
    return [recent, older || distant];
  }};
}

// One call per body tick. A new goal can resample receptors many times between ticks.
export function implant(seed, history = true, extended = false) {
  const brain = new Brain(seed, {history, memory: extended ? extendedMemory(seed) : undefined}), needs = new Needs();
  const [gain, bias] = onset(seed);
  let last, above = false, age = Infinity, remaining = 0, command = 0;
  return (scent, cover, effort) => {
    const change = Math.abs(scent - (last ?? scent));
    last = scent;
    const high = gain * change + bias > 0;
    age++;
    const pulse = high && !above && age >= 6;
    above = high;
    if (pulse) { age = 0; remaining = 0; command = 0; }
    // Continuous shelter contact pays back the donor's exposure clock.
    // Convert full-scale signed choice (100) to the donor's wheel scale (255).
    const choice = brain.step(pulse, needs.step(cover / 60, effort * 100 / 255));
    // Port the pilot's commitment duration to a moving scent axis. A shell
    // transition can outlast the entire original seven-tick motor burst.
    if (choice.motor && !remaining) {
      command = choice.motor;
      remaining = 70;
    }
    const gainNow = remaining ? command / 100 : 1 - choice.rest;
    const out = {...choice, change, gainNow, age, history, command, remaining};
    if (remaining) remaining--;
    return out;
  };
}
