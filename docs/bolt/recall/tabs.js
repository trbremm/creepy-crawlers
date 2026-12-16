const bar = document.querySelector('.bolt-tabs');
const tabs = [...bar.querySelectorAll('[role="tab"]')];
const panel = tab => document.getElementById(tab.getAttribute('aria-controls'));
const tabFor = hash => tabs.find(tab => '#' + panel(tab).id === hash);
let selected;

function show(tab, { updateURL = false, focus = false } = {}) {
  if (selected && selected !== tab) panel(selected).dispatchEvent(new Event('bolt:tabhide'));
  for (const candidate of tabs) {
    const active = candidate === tab;
    candidate.setAttribute('aria-selected', String(active));
    candidate.tabIndex = active ? 0 : -1;
    panel(candidate).hidden = !active;
  }
  selected = tab;
  const hash = '#' + panel(tab).id;
  if (updateURL && location.hash !== hash) history.pushState(null, '', hash);
  if (focus) tab.focus({ preventScroll: true });
}

function syncURL() {
  const tab = tabFor(location.hash) ?? tabs[0];
  const focusInOutgoing = selected && selected !== tab &&
    (selected === document.activeElement || panel(selected).contains(document.activeElement));
  show(tab, { focus: focusInOutgoing });
}

for (const tab of tabs) tab.addEventListener('click', () => show(tab, { updateURL: true }));
bar.addEventListener('keydown', event => {
  const index = tabs.indexOf(event.target);
  if (index < 0) return;
  const next = {
    ArrowLeft: (index + tabs.length - 1) % tabs.length,
    ArrowRight: (index + 1) % tabs.length,
    Home: 0,
    End: tabs.length - 1,
  }[event.key];
  if (next === undefined) return;
  event.preventDefault();
  show(tabs[next], { updateURL: true, focus: true });
});

document.querySelector('.bolt-panels').addEventListener('click', event => {
  const link = event.target.closest('a[href^="#"]');
  const tab = link && tabFor(link.hash);
  if (!tab || event.defaultPrevented || event.button || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
  event.preventDefault();
  show(tab, { updateURL: true, focus: true });
});

window.addEventListener('hashchange', syncURL);
syncURL();
