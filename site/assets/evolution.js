/* Progressive enhancement: all records are present in the static HTML. */
(function () {
  'use strict';
  function normalize(value) { return String(value).normalize('NFKC').toLowerCase().trim(); }
  function matches(text, status, query, filter) {
    return (filter === 'all' || status === filter) && normalize(query).split(/\s+/).every(term => normalize(text).includes(term));
  }
  if (typeof module === 'object' && module.exports) module.exports = {matches};
  if (typeof document === 'undefined') return;
  const root = document.getElementById('evolution');
  if (!root) return;
  const controls = document.getElementById('evo-controls');
  const search = document.getElementById('evo-search');
  const filter = document.getElementById('evo-filter');
  const count = document.getElementById('evo-count');
  const empty = document.getElementById('evo-empty');
  const records = [...root.querySelectorAll('[data-evo-status]')];
  const tracks = [...root.querySelectorAll('.evo-track')];
  const history = root.querySelector('.evo-history');
  const heading = document.getElementById('evo-history-heading');
  function update() {
    let visible = 0;
    for (const record of records) {
      record.hidden = !matches(record.dataset.evoSearch, record.dataset.evoStatus, search.value, filter.value);
      if (!record.hidden) visible++;
    }
    for (const track of tracks) track.hidden = !track.querySelector('[data-evo-status]:not([hidden])');
    heading.hidden = history.hidden = !history.querySelector('[data-evo-status]:not([hidden])');
    count.textContent = String(visible); empty.hidden = visible !== 0;
  }
  search.addEventListener('input', update); filter.addEventListener('change', update);
  document.getElementById('evo-reset').addEventListener('click', () => {search.value = ''; filter.value = 'all'; update(); search.focus();});
  function revealTarget() {
    const hash = location.hash.slice(1);
    if (!hash.startsWith('evo-')) return;
    const target = document.getElementById(hash);
    if (target && (target.hidden || target.closest('[hidden]'))) {
      search.value = ''; filter.value = 'all'; update(); target.scrollIntoView();
    }
  }
  window.addEventListener('hashchange', revealTarget);
  controls.hidden = false; update(); revealTarget();
})();
