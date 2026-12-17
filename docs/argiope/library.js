const search = document.getElementById('find');
const cards = Array.from(document.querySelectorAll('[data-terms]'));
function filterLibrary() {
  const words = search.value.toLowerCase().trim().split(/\s+/);
  for (const card of cards) {
    card.hidden = !words.every(word => (card.dataset.terms + " " + card.textContent).toLowerCase().includes(word));
  }
  document.getElementById('count').textContent = cards.filter(c => !c.hidden).length + ' of ' + cards.length;
}
search.addEventListener('input', filterLibrary);
filterLibrary();
