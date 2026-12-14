// The body read backwards: the same four rules as autobrain/causal/rules.py, for the page.
// docs/autobrain/check_chain.cjs replays every creature against the Python result (chain-data.js).
(function (root) {
  function links(overlay) {
    const mv = {};
    for (const s in overlay.moved_by || {}) mv[s] = overlay.moved_by[s].map(x => ({ by: x.by, part: x.part || 'all', through: x.through || 'all' }));
    return mv;
  }
  function reachesAction(s, mv, actions, seen) {
    for (const x of mv[s] || []) {
      if (actions.includes(x.by)) return true;
      if (!seen.includes(x.by) && reachesAction(x.by, mv, actions, seen.concat([s]))) return true;
    }
    return false;
  }
  function reachable(s, mv, actions, seen) {
    let out = [];
    for (const x of mv[s] || []) {
      if (actions.includes(x.by)) out.push(x.by);
      else if (!seen.includes(x.by)) out = out.concat(reachable(x.by, mv, actions, seen.concat([s])));
    }
    return [...new Set(out)];
  }
  // card: {name, senses: {name: code}, actions: [names]}
  function grow(card, overlay, flat, skip) {
    const senses = card.senses, actions = card.actions, mv = links(overlay), lines = [], trace = [];
    const wants = new Map(), targets = {};
    const line = (scope, id, does, ins, outs) => lines.push({ want: '/' + card.name + '/' + scope + '/' + id, does, senses: ins.slice(), acts: outs.slice() });
    for (const need of overlay.needs || []) {
      if ((skip || []).includes(need.what)) continue;
      const sense = need.keep || (need.approach === true ? need.sensed_by : null);
      if (sense == null || !(sense in senses)) { trace.push(need.what + ': no rule'); continue; }
      const also = (need.also_sensed_by || []).filter(s => s in senses);
      for (const s of [sense].concat(also)) {
        if (senses[s] === 'ring') {
          const e = 'e_' + s;
          if (!lines.some(l => l.acts.length === 1 && l.acts[0] === e)) line('head', 'locate_' + s, 'locate', [s], [e]);
          if (!wants.has('entry ' + s)) wants.set('entry ' + s, []);
          if (!wants.get('entry ' + s).includes(e)) wants.get('entry ' + s).push(e);
        } else {
          if (!wants.has('rung ' + s)) wants.set('rung ' + s, []);
          const at = need.at;
          if (typeof at === 'string') (targets[s] = targets[s] || []).push(at);
          else if (at && typeof at === 'object' && !Array.isArray(at) && 'need' in at) (targets[s] = targets[s] || []).push('m_' + at.need.replace(/ /g, '_'));
        }
      }
    }
    const order = () => {
      const needs = overlay.needs || [];
      if (needs.some(n => 'after' in n)) line('head', 'sequence', 'sequence', [...new Set(needs.filter(n => n.done_when in senses).map(n => n.done_when))], ['mode']);
      return { lines, trace };
    };
    if (flat) {
      for (const [key, ws0] of wants) {
        const [kind, s] = key.split(' '); let ws = ws0;
        const acts = reachable(s, mv, actions, []);
        if (kind === 'rung') { line('body', 'keep_' + s, 'add', (targets[s] || []).concat([s]), ['w_' + s]); ws = ['w_' + s]; }
        if (acts.length) line('body', 'drive_' + s, 'relay', ws, acts);
      }
      return order();
    }
    const incoming = {}, queue = [];
    for (const [key, ws] of wants) {
      const [kind, s] = key.split(' ');
      if (kind === 'rung') { incoming[s] = incoming[s] || []; queue.push(s); continue; }
      for (const x of mv[s] || []) {
        if (x.by in senses && reachesAction(x.by, mv, actions, [])) {
          incoming[x.by] = incoming[x.by] || [];
          for (const w of ws) if (!incoming[x.by].includes(w)) incoming[x.by].push(w);
          queue.push(x.by);
        }
      }
      const direct = (mv[s] || []).filter(x => actions.includes(x.by)).map(x => x.by);
      if (direct.length) line('body', 'drive_' + s, 'relay', ws, direct);
    }
    const seen = [], above = {};
    while (queue.length) {
      const s = queue.shift();
      if (seen.includes(s)) continue;
      seen.push(s); above[s] = above[s] || new Set();
      for (const x of mv[s] || []) {
        const m = x.by;
        if (!(m in senses) || m === s || above[s].has(m) || !reachesAction(m, mv, actions, [])) continue;
        incoming[m] = incoming[m] || [];
        if (!incoming[m].includes('w_' + s)) incoming[m].push('w_' + s);
        above[m] = above[m] || new Set();
        for (const a of above[s]) above[m].add(a);
        above[m].add(s);
        for (const d in above) if (above[d].has(m)) for (const a of above[m]) above[d].add(a);
        queue.push(m);
      }
    }
    const ordered = seen.map((s, i) => [s, i]).sort((a, b) => (above[a[0]].size - above[b[0]].size) || (a[1] - b[1])).map(x => x[0]);
    for (const s of ordered) {
      if (!reachesAction(s, mv, actions, [])) { trace.push('rung ' + s + ': no action can be reached'); continue; }
      line('body', 'rung_' + s, 'add', (incoming[s] || []).concat(targets[s] || [], [s]), ['w_' + s]);
      const direct = [...new Set((mv[s] || []).filter(x => actions.includes(x.by)).map(x => x.by))];
      if (direct.length) line('body', 'drive_' + s, 'relay', ['w_' + s], direct);
    }
    return order();
  }
  // a grown line matches a hand line: same verb and same card ports (2), or same card ports only (1)
  function match(grown, hand, card) {
    const names = new Set(Object.keys(card.senses).concat(card.actions));
    const ports = l => l.senses.concat(l.acts).filter(p => names.has(p)).sort().filter((p, i, a) => a.indexOf(p) === i).join(' ');
    const free = grown.map((_, j) => j), marks = hand.map(() => 0), pair = {};
    for (const [level, sameVerb] of [[2, true], [1, false]]) {
      hand.forEach((h, i) => {
        if (marks[i]) return;
        const hp = ports(h);
        for (const j of free) {
          const g = grown[j];
          const ok = hp === '' ? (sameVerb && g.does === h.does && g.senses.join() === h.senses.join() && g.acts.join() === h.acts.join())
            : (ports(g) === hp && ((g.does === h.does) === sameVerb));
          if (ok) { marks[i] = level; pair[i] = j; free.splice(free.indexOf(j), 1); break; }
        }
      });
    }
    return { marks, pair, unmatched: free };
  }
  const api = { grow, match };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.Chain = api;
})(typeof window !== 'undefined' ? window : globalThis);
