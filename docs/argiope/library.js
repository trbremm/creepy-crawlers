// The text search stays available without the optional recursive hive.
const byId = id => document.getElementById(id);
const search = byId('find');
const cards = Array.from(document.querySelectorAll('[data-terms]'));
const studies = JSON.parse(byId('studies').textContent);
const guide = byId('guide'), desk = byId('desk');
const historySteps = [];
const names = new Map(studies.map(s => [s.id,s]));
let question = null;

function element(tag, value) {
  const node = document.createElement(tag);
  node.textContent = value;
  return node;
}

function comparison(rows) {
  const pair = byId('study-pair');
  pair.replaceChildren();
  if (!rows.length) return;
  const left = document.createElement('article');
  const right = document.createElement('article');
  pair.append(left,right);

  function show(parent, options, label, picked, onChange) {
    const field = element('label',label);
    const select = document.createElement('select');
    for (const s of options) select.add(new Option(s.title,s.id));
    select.value = picked.id;
    field.append(select);
    const body = document.createElement('div');
    parent.replaceChildren(field,body);
    function paint() {
      const s = names.get(select.value);
      body.replaceChildren(element('h3',s.question));
      for (const [title,value] of [['Try',s.action],['Control',s.control],['Limits',s.limits]]) {
        const p = element('p','');
        p.append(element('strong',title+' · '), value);
        body.append(p);
      }
      const finding = element('details','');
      finding.append(element('summary',s.site?'Inspect the instrument':'Reveal one recorded result'),element('p',s.finding.join(' · ')));
      body.append(finding);
      if (s.toy !== s.lab) {
        const play = element('a','Try it');
        play.href = s.toy;
        body.append(play,' · ');
      }
      const link = element('a','Inspect the evidence →');
      link.href = s.lab;
      body.append(link);
      onChange(s);
    }
    select.addEventListener('change',paint);
    paint();
  }

  show(left,rows,'Study in your results',rows[0],first => {
    const others = studies.filter(s => s.id !== first.id);
    if (!others.length) return;
    const shared = s => s.parts.filter(part => first.parts.includes(part));
    const linked = s => first.related.includes(s.id) || s.related.includes(first.id);
    const score = s => Number(linked(s))*100 + shared(s).length;
    others.sort((a,b) => score(b)-score(a) || a.id.localeCompare(b.id));
    const reason = element('p','');
    show(right,others,'Compare with any study',others[0],second => {
      const parts = shared(second);
      reason.textContent = parts.length ? 'Shared parts · '+parts.join(' · ') :
        linked(second) ? 'Linked by the experiment author.' : 'No declared link or shared part. Compare the controls.';
    });
    right.insertBefore(reason,right.lastChild);
  });
}

// Sort observable properties by the largest group that could remain.
// The hive never sees results, control text or a user's past selections.
function narrow(matches) {
  const models = studies.filter(s => matches.has(s.id)).map(s => ({
    id:s.id, traits:new Set(['Looking for a '+s.status+'?', ...s.parts.map(x=>'Does it use “'+x+'”?')])
  }));
  const predict = (m,key) => m.traits.has(key);
  const excluded = new Set(historySteps.map(x=>x.input));
  const examples = historySteps.filter(x=>x.observed !== null);
  const remaining = models.filter(m=>examples.every(e=>predict(m,e.input)===e.observed));
  const counts = new Map();
  for (const m of remaining) for (const trait of m.traits)
    if (!excluded.has(trait)) counts.set(trait,(counts.get(trait)||0)+1);
  const worst = k => Math.max(counts.get(k), remaining.length-counts.get(k));
  const probes = Array.from(counts.keys()).sort((a,b)=>worst(a)-worst(b)||a.localeCompare(b));
  // Keep the full set. The hive only needs two witnesses to confirm the
  // best separating question. Never drop candidates beyond its 128 limit.
  const decision = {candidates:remaining,ask:null};
  if (remaining.length > 1 && historySteps.length < 64 && probes.length) {
    const lead = probes[0];
    const other = remaining.find(m=>predict(m,lead)!==predict(remaining[0],lead));
    const pool = models.length<=128 ? models : other ? [remaining[0],other] : [];
    if (pool.length) decision.ask = Hive.investigate({models:pool,examples,predict,probes:probes.slice(0,64)}).ask;
  }
  question = decision.ask;
  const size = decision.candidates.length;
  byId('prompt').textContent = question ?
    question+'   Yes ('+counts.get(question)+') · No ('+(size-counts.get(question))+')' :
    size === 0 ? 'No matching studies. Reset or change the search.' :
    size === 1 ? 'One study fits. Try its control.' :
    'No further question selected. Compare the remaining studies.';
  for (const id of ['yes','no','skip']) byId(id).disabled = !question;
  byId('undo').disabled = !historySteps.length;
  comparison(decision.candidates.map(m=>names.get(m.id)));
  return new Set(decision.candidates.map(m=>m.id));
}

function filterLibrary() {
  const words = search.value.toLowerCase().trim().split(/\s+/);
  const matching = cards.filter(card=>words.every(word=>
    (card.dataset.terms+' '+card.textContent).toLowerCase().includes(word)));
  const visible = desk.hidden ? new Set(matching) : narrow(new Set(matching.map(c=>c.dataset.study)));
  for (const card of cards) card.hidden = !visible.has(desk.hidden ? card : card.dataset.study);
  byId('count').textContent = visible.size+' of '+(desk.hidden ? cards.length : studies.length+' studies');
  search.dispatchEvent(new Event('filtered'));
}
function reset() {
  historySteps.length = 0;
  filterLibrary();
}
guide.hidden = !studies.length || typeof Hive === 'undefined';
guide.onclick = () => {
  desk.hidden = !desk.hidden;
  guide.textContent = desk.hidden ? 'Explore studies' : 'All pages';
  guide.setAttribute('aria-expanded', String(!desk.hidden));
  reset();
  if (!desk.hidden) desk.scrollIntoView({block:'start'});
};
for (const [id,observed] of [['yes',true],['no',false],['skip',null]]) {
  byId(id).onclick = () => {
    if (!question) return;
    historySteps.push({input:question,observed});
    filterLibrary();
  };
}
byId('clear').onclick = () => {search.value = ''; reset();};
byId('undo').onclick = () => {historySteps.pop(); filterLibrary();};
search.addEventListener('input',reset);
window.addEventListener('pageshow',reset);
filterLibrary();
