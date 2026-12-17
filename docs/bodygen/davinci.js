// DaVinci builds a plan once. The solver and the drawing share that plan.
(function (root) {
  'use strict';
  function build({ card, shape }) {
    const n = card.body.segments;
    if (!Number.isSafeInteger(n) || n < 1) throw Error('Expected a positive segment count');
    const swim = card.body.locomotion === 'undulate';
    const dimensions = swim
      ? [shape.head?.length, shape.head?.width, shape.spine.tail_fin ?? 1]
      : [shape.spine.width, shape.limbs?.length];
    dimensions.push(shape.spine.piece_length, shape.unit_m ?? 1);
    if (!dimensions.every(x => Number.isFinite(x) && x > 0)) throw Error('Invalid body dimensions');
    if (!['plain', 'mirrored', undefined].includes(shape.spine.axis)) throw Error('Unknown joint axis');
    const plan = root.BodyGen.grow(card, shape);
    if (plan.problems.length) throw Error(plan.problems.join(', '));
    return plan;
  }

  // Resize the driven port together with the spine. Keep the source card intact.
  function fish(source, { segments = source.card.body.segments, head = {}, spine = {} } = {}) {
    const { card, shape } = source;
    if (card.body.locomotion !== 'undulate' || card.actions.bends.size !== card.body.segments)
      throw Error('Expected one bend per fish segment');
    return {
      card: { ...card, body: { ...card.body, segments },
        actions: { ...card.actions, bends: { ...card.actions.bends, size: segments } } },
      shape: { ...shape, head: { ...shape.head, ...head }, spine: { ...shape.spine, ...spine } }
    };
  }

  function drawFish(kit, body, project, options) {
    const [x, y] = project([body.x, body.y]);
    // The solver stores physical angles. BodyDraw takes pre-axis commands.
    const bends = body.bends[0].map((v, i) => v * body.plan.joints[i].axis);
    root.BodyDraw.drawPlan(kit, body.plan, { x, y, th: body.th, bends }, options);
  }

  // Shell markings follow the centres of the plates as the toy curls.
  function shell(kit, plan, rx, ry) {
    plan.pieces.forEach((piece, index) => {
      const offset = piece.at[0] / plan.nose[0] * rx * 0.805;
      kit.curve([[offset - 4, -ry], [offset + 2, -ry * 0.51], [offset + 3, 0],
        [offset + 2, ry * 0.58], [offset - 5, ry]], { w: 1.6, a: 0.68, seed: 89 - index });
    });
  }

  root.DaVinci = { build, fish, drawFish, shell };
})(globalThis);
