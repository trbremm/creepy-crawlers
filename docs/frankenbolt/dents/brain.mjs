// The T1 ring worker of pandora/rings.mjs around the seam core: two bit rings write the felt velocity
// and their slices feed the ring_memory port. Same composition as frankenbolt-dents/trace.mjs.
export function grow(develop, engine, board, saved) {
  const {gene, consts, part} = board.memory;
  engine.load(consts);
  const {rings, ...state} = saved ?? {};
  const core = develop(board, saved ? state : undefined);
  const cells = gene.axes.map((_, i) => {
    const cell = new engine.BitRing(part, gene.slices);
    if (rings) { cell.ha.set(rings[i][0]); cell.hb.set(rings[i][1]); }
    return cell;
  });
  return {
    sense(sample, cut = {}) {
      const ports = {...sample.ports};
      const memory = cells.flatMap((cell, i) => cell.step(Math.tanh(sample.velocity[i] / gene.write_scale)));
      if (!cut.rings) ports.ring_memory = memory;
      return {...core.sense({...sample, ports}, cut), memory};
    },
    save() { return {...core.save(), rings: cells.map(c => [Array.from(c.ha), Array.from(c.hb)])}; }
  };
}
