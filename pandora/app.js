const thread = document.querySelector('#thread');
const input = document.querySelector('input');
let choices = [];
let busy = false;

function turn(author, message, detail = false) {
  const block = document.createElement('article');
  block.className = author === 'You' ? 'user' : detail ? 'detail' : '';
  const label = document.createElement('small');
  label.textContent = author;
  const body = document.createElement('p');
  body.textContent = message;
  block.append(label, body);
  document.querySelector('#emptyChat').hidden = true;
  document.querySelector('#conversation').append(block);
  block.scrollIntoView({block:'nearest'});
  return block;
}

async function ask(message) {
  if (busy || !message) return;
  busy = true;
  selectView('chat');
  document.querySelector('form button').disabled=true;
  input.value = '';
  turn('You', message);
  try {
    const response = await fetch('/chat', {
      method: 'POST', headers: {'Content-Type':'application/json'},
      body: JSON.stringify({message, previous:choices})
    });
    if (!response.ok) throw Error(response.status);
    const data = await response.json();
    if (data.need) refreshNeeds();
    document.querySelector('#count').textContent = data.size + ' local entries';
    choices = data.choices;
    const block = turn('Pandora', data.answer, data.answer.length > 420);
    if (message==='/words' || message.startsWith('/words ') || data.answer.startsWith('Proposed meaning #')) {
      for (const [label,request] of [['Review proposals','/words pending'],
           ['Recurring words','/words recurring'],['All meanings','/words list']]) {
        const button=add(block,'button',label);
        button.dataset.q=request;
      }
    }
    for (const row of data.proposals || []) {
      const item=add(block,'p','#'+row.id+' · '+row.phrase+' = '+row.meaning+' ('+row.source+')');
      for (const [label,op] of [['Approve','approve'],['Forget','forget']]) {
        const button=add(item,'button',label+' #'+row.id);
        button.onclick=()=>{
          if(busy)return;
          for(const b of item.querySelectorAll('button'))b.disabled=true;
          ask('/words '+op+' '+row.id);
        };
      }
    }
    choices.forEach((name, i) => {
      const button = document.createElement('button');
      button.textContent = (i + 1) + ' · ' + name;
      button.dataset.q = name;
      block.append(button);
    });
    if (choices.length === 0 && /^[A-Z]+: /.test(data.answer)) {
      const copy = document.createElement('button');
      copy.textContent = 'Copy brief';
      copy.onclick = async () => {
        try {
          await navigator.clipboard.writeText(data.answer);
          copy.textContent = 'Copied';
        } catch { copy.textContent = 'Select the text above to copy'; }
      };
      block.append(copy);
    }
    block.scrollIntoView({block: block.offsetHeight > thread.clientHeight ? 'start' : 'nearest'});
  } catch {
    turn('Pandora', 'Could not get a reply. Check the local server and try again.');
    input.value = message;
  } finally {
    busy = false;
    document.querySelector('form button').disabled=false;
    input.focus({preventScroll:true});
  }
}

document.addEventListener('click', event => {
  if (event.target.dataset.view) selectView(event.target.dataset.view);
  if (event.target.dataset.q) {
    ask(event.target.dataset.q);
  }
});
document.querySelector('form').onsubmit = event => {
  event.preventDefault();
  ask(input.value.trim());
};

const appeal = document.querySelector('#appeal');
const records = document.querySelector('#records');
const statusLine = document.querySelector('#needsStatus');
const backlog = document.querySelector('#backlog');

function add(parent, tag, text) {
  const item = document.createElement(tag);
  item.textContent = text;
  parent.append(item);
  return item;
}

async function needsCall(action, id) {
  const response = await fetch('/needs', action ? {
    method: 'POST', headers: {'Content-Type':'application/json'},
    body: JSON.stringify({action,id})
  } : {});
  if (!response.ok) throw Error('Backlog unavailable');
  const data = await response.json();
  if (data.error) throw Error(data.error);
  return data;
}

function controls(box, row) {
  if (row.request) {
    add(box,'button','Copy request').onclick = async () => {
      try {
        await navigator.clipboard.writeText(row.request);
        statusLine.textContent = 'Copied locally';
      } catch {
        statusLine.textContent = 'Select the request to copy it.';
      }
    };
  }
  if (row.state === 'resolved') return;
  add(box,'button',row.state === 'dormant' ? 'Resume and review' : 'Review locally')
    .onclick = () => refreshNeeds('review',row.id);
  if (row.state !== 'dormant') {
    add(box,'button','Defer').onclick = () => refreshNeeds('defer',row.id);
  }
}

let updating=false;
async function refreshNeeds(action, id) {
  if(updating)return;
  updating=true;
  const opened=new Set([...records.querySelectorAll(':scope > details[open]')].map(e=>e.dataset.id));
  document.querySelectorAll('#needs button').forEach(b=>b.disabled=true);
  statusLine.textContent = action === 'review' ? 'Consulting the local hive…' : '';
  try {
    const rows = await needsCall(action,id);
    document.querySelector('#openCount').textContent=rows.filter(r=>!['dormant','resolved'].includes(r.state)).length;
    records.replaceChildren();
    appeal.replaceChildren();
    const top = rows.find(row => row.request);
    if (top) {
      add(appeal,'small','Request #'+top.id+' · '+top.attempts+(top.attempts===1?' attempt':' attempts'));
      add(appeal,'h3',top.goal);
      add(appeal,'p',top.question);
      controls(appeal,top);
    } else if (rows.some(row => row.state === 'open')) {
      const pending = rows.find(row => row.state === 'open');
      add(appeal,'p','Open for review · ' + pending.goal);
      controls(appeal,pending);
    } else {
      add(appeal,'p',rows.length ? 'No outstanding request for help.' : 'No attempts recorded yet.');
    }
    backlog.querySelector('summary').textContent = 'Developmental backlog · ' + rows.length;
    for (const row of rows) {
      const item = add(records,'details','');
      item.dataset.id=String(row.id);
      item.dataset.state=row.state;
      item.open = row.id === id || opened.has(item.dataset.id);
      add(item,'summary','#' + row.id + ' · ' + row.state + ' · ' + row.goal);
      add(item,'p',row.attempts + ' attempts · ' + row.blocked + ' linked · priority ' + row.priority);
      add(item,'p',row.request || [row.evidence,row.need,row.test].filter(Boolean).join('\n') || 'Awaiting review');
      if (row.candidate) add(item,'p','Possible supplier · ' + row.candidate);
      if (row.unstable) add(item,'p','Supplier changed with menu order. Request remains open.');
      if (row.lead) add(item,'p','Experimental lead only · ' + row.lead);
      if (row.promotion) add(item,'p','Owner review requested · ' + row.promotion);
      if (row.cycle) add(item,'p','Circular dependency rejected. Inspect the history.');
      if (row.revisit) add(item,'p','A related need was resolved. Retry the original goal.');
      for (const edge of row.links) {
        const link = edge.relation === 'shared' ? 'may share a need with' : 'may require';
        add(item,'p','#' + edge.dependent + ' ' + link + ' #' + edge.prerequisite + ' · ' + edge.reason);
      }
      controls(item,row);
      const history = add(item,'details','');
      add(history,'summary','Inspect attempts and evidence');
      history.ontoggle = async () => {
        if (!history.open || history.querySelector('pre')) return;
        try {
          const [full] = await needsCall('show',row.id);
          add(history,'pre',JSON.stringify(full.history,null,2));
        } catch (e) { statusLine.textContent = e.message; }
      };
    }
    document.querySelector('#stateFilter').dispatchEvent(new Event('change'));
    statusLine.textContent = action ? 'Updated #' + id : '';
  } catch (e) {
    statusLine.textContent = e.message;
  } finally {
    updating=false;
    document.querySelectorAll('#needs button').forEach(b=>b.disabled=false);
  }
}


const library = document.querySelector('#library');
function selectView(name) {
  const home = !['lab','shelf'].includes(name);
  document.querySelector('main').dataset.active=name;
  document.querySelector('#clear').hidden=name!=='chat';
  if(name==='needs') backlog.open=true;
  if(name==='home') backlog.open=false;
  thread.scrollTop=0;
  if(name==='chat')thread.scrollTop=thread.scrollHeight;
  thread.hidden = !home;
  document.querySelector('#composer').hidden = !home;
  library.hidden = home;
  library.scrollTop = 0;
  document.querySelector('#viewTitle').textContent =
    {home:'Overview',chat:'Chat',needs:'Needs',sessions:'Sessions',shelf:'Shelf',lab:'Laboratory'}[name];
  for (const button of document.querySelectorAll('[data-view]')) {
    if (button.dataset.view === name) button.setAttribute('aria-current','page');
    else button.removeAttribute('aria-current');
  }
  for (const id of ['shelf','lab']) document.getElementById(id).hidden = id !== name;
  document.querySelectorAll('[data-view]').forEach(b=>{if(b.dataset.view===name)b.scrollIntoView({block:'nearest',inline:'nearest'})});
}

function displayRecord(container, card, lab = false) {
  const panel = add(container,'details','');
  const summary = add(panel,'summary','');
  add(summary,'strong',card.name);
  add(summary,'span',lab ? card.evidence.verdict + ' · ' + card.evidence.test : card.contract);
  if (!card.available) add(panel,'p','Some sources are missing in this checkout.');
  add(panel,'p',card.ambition + ' · ' + card.supplier);
  if (!lab) {
    add(panel,'p','Used by ' + card.consumers);
    add(panel,'p',card.cost);
  }
  add(panel,'p',card.limits);
  if (lab) {
    const evidence = card.evidence;
    const runs = evidence.runs;
    if (runs) {
      add(panel,'p',[
        evidence.changed ? 'Output changed on removal.' : 'Output survived removal.',
        evidence.same_as_replacement ? 'The simpler comparison matched.' : 'The simpler comparison differed.',
        evidence.restored ? 'Restoration reproduced the output.' : 'Restoration did not reproduce it.'
      ].join(' '));
      const row = add(panel,'div','');
      const output = add(panel,'pre','');
      const show = mode => {
        for (const child of row.children) {
          child.setAttribute('aria-pressed',String(child.textContent === mode));
        }
        output.textContent = JSON.stringify(runs[mode],null,2);
      };
      for (const mode of Object.keys(runs)) {
        add(row,'button',mode).onclick = () => show(mode);
      }
      show('present');
    } else if (evidence.interventions) {
      add(panel,'pre',JSON.stringify(evidence.interventions,null,2));
    }
  } else {
    add(panel,'pre','python -m pandora ' + card.demo);
    if (card.id === 'frankenbolt') add(panel,'a','Open Frankenbolt').href='/bolt';
    if (card.area !== 'library') {
      add(panel,'button','See evidence').onclick = () => {
        selectView('lab');
        const target = document.getElementById('evidence-' + card.id);
        target.open = true;
        target.scrollIntoView({block:'start'});
      };
    }
  }
  if (lab) panel.id = 'evidence-' + card.id;
  add(panel,'p',card.files.join(' · '));
}

async function showInventory() {
  const organs = document.querySelector('#organs');
  try {
    const response = await fetch('/anatomy');
    if (!response.ok) throw Error(response.status);
    const rows = await response.json();
    for (const area of ['living','support','shelf','library']) {
      const host = area === 'shelf' ? document.querySelector('#specialists') :
        area === 'library' ? document.querySelector('#archive') : organs;
      const group = rows.filter(r=>r.area===area);
      if (host === organs && group.length) add(host,'small',group[0].area_name);
      for (const row of group) {
        displayRecord(host,row);
        if (area !== 'library') displayRecord(document.querySelector('#comparisons'),row,true);
      }
    }
  } catch {
    for (const host of [organs,document.querySelector('#archive'),document.querySelector('#specialists')]) {
      add(host,'p','Local inventory unavailable. Try python -m pandora audit.');
    }
  }
}
showInventory();

