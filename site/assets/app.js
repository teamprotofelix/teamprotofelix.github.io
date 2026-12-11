'use strict';
(() => {
  const tr=s=>window.tpfT?.(s)??s;
  const root = document.documentElement, theme = document.querySelector('#theme');
  if (theme) {
    let t = 'system'; try { t = localStorage.getItem('tpf-theme') || 'system'; } catch {}
    if (!['system','light','dark'].includes(t)) t = 'system';
    root.dataset.theme = t; theme.value = t;
    theme.addEventListener('change', () => { root.dataset.theme = theme.value; try { localStorage.setItem('tpf-theme',theme.value); } catch {} });
  }
  const search = document.querySelector('#search'); if (!search) return;
  const projects = [...document.querySelectorAll('.project')];
  const buttons = [...document.querySelectorAll('.filters button')];
  const results = document.querySelector('#results'), empty = document.querySelector('#empty');
  const domain = document.querySelector('#research-domain'), method = document.querySelector('#research-method'), stage = document.querySelector('#research-stage');
  let cat = 'all';
  const norm = s => s.normalize('NFKC').toLocaleLowerCase().trim();
  const matches = (values, selected) => selected === 'all' || values.split(' ').includes(selected);
  function render() {
    const q = norm(search.value).split(/\s+/).filter(Boolean); let n = 0;
    for (const el of projects) {
      const haystack = norm(el.textContent + ' ' + (el.dataset.search||'') + ' ' + el.dataset.research + ' ' + el.dataset.methods + ' ' + el.dataset.stage);
      const show = (cat === 'all' || el.dataset.category === cat) && matches(el.dataset.research,domain.value) && matches(el.dataset.methods,method.value) && (stage.value === 'all' || el.dataset.stage === stage.value) && q.every(word => haystack.includes(word));
      el.hidden = !show; if (show) n++;
    }
    for (const b of buttons) b.setAttribute('aria-pressed',String(b.dataset.filter === cat));
    results.textContent = `${n} / ${projects.length}${tr('개 프로젝트')}`; empty.hidden = n !== 0;
  }
  function reset() { search.value = ''; cat = 'all'; domain.value = method.value = stage.value = 'all'; }
  for (const b of buttons) b.addEventListener('click', () => { cat = b.dataset.filter; render(); });
  for (const a of document.querySelectorAll('[data-domain]')) a.addEventListener('click', () => { reset(); cat = a.dataset.domain; render(); });
  for (const a of document.querySelectorAll('[data-atlas]')) a.addEventListener('click', () => { reset(); domain.value = a.dataset.atlas; render(); });
  for (const a of document.querySelectorAll('[data-show-project]')) a.addEventListener('click', () => { reset(); render(); });
  for (const f of [domain,method,stage]) f.addEventListener('change',render);
  search.addEventListener('input',render);
  document.querySelector('#reset').addEventListener('click', () => { reset(); render(); search.focus(); });
  const questionDomain = document.querySelector('#question-domain');
  const questions = [...document.querySelectorAll('.question-card')];
  function renderQuestions() {
    let n = 0;
    for (const q of questions) { const show = matches(q.dataset.questionDomains, questionDomain.value); q.hidden = !show; if(show) n++; }
    document.querySelector('#question-results').textContent = `${n} / ${questions.length}${tr('개 질문')}`;
    document.querySelector('#question-empty').hidden = n !== 0;
  }
  questionDomain.addEventListener('change',renderQuestions);
  for (const a of document.querySelectorAll('[data-question-domain]')) a.addEventListener('click', () => { questionDomain.value = a.dataset.questionDomain; renderQuestions(); });
  // Preserve direct deep links and back/forward even after filters hide a target.
  window.addEventListener('hashchange', () => {
    let target; try { target = document.getElementById(decodeURIComponent(location.hash.slice(1))); } catch { return; }
    if (target?.matches('.project[hidden]')) { reset(); render(); target.scrollIntoView(); }
    if (target?.matches('.question-card[hidden]')) { questionDomain.value = 'all'; renderQuestions(); target.scrollIntoView(); }
  });
  render(); renderQuestions();
})();
