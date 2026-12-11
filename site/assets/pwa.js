'use strict';
(() => {
  const install = document.querySelector('#pwa-install');
  const update = document.querySelector('#pwa-update');
  const state = document.querySelector('#pwa-state');
  if (!install || !update || !state) return;
  let promptEvent = null;
  let reg = null;
  let reloadOnChange = false;
  const standalone = () => matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
  const setState = text => { state.textContent = text; };
  const refresh = () => {
    install.hidden = standalone() || !promptEvent;
    if (!navigator.onLine) setState('오프라인 · 저장된 HQ 자료만 이용할 수 있습니다.');
    else if (standalone()) setState('앱 모드 · 외부 서비스는 인터넷 연결이 필요합니다.');
    else if (navigator.serviceWorker?.controller) setState('HQ 오프라인 준비 완료 · 외부 서비스 제외');
    else setState('온라인 · 오프라인 저장은 브라우저 지원 및 최초 준비 완료 후 가능합니다.');
  };
  window.addEventListener('beforeinstallprompt', event => { event.preventDefault(); promptEvent = event; refresh(); });
  window.addEventListener('appinstalled', () => { promptEvent = null; refresh(); });
  install.addEventListener('click', async () => {
    if (!promptEvent) return;
    const pending = promptEvent; promptEvent = null; install.hidden = true;
    try { await pending.prompt(); await pending.userChoice; } catch { /* menu instructions remain available */ }
    refresh();
  });
  window.addEventListener('online', refresh); window.addEventListener('offline', refresh);
  if ('serviceWorker' in navigator && window.isSecureContext) {
    const sw = navigator.serviceWorker;
    const reveal = () => { update.hidden = !(reg?.waiting && sw.controller); };
    sw.addEventListener('controllerchange', () => {
      refresh(); reveal();
      // All already-controlled HQ tabs reload to avoid mixing snapshot versions.
      if (reloadOnChange) location.reload();
      reloadOnChange = !!sw.controller;
    });
    reloadOnChange = !!sw.controller;
    update.addEventListener('click', () => { if (reg?.waiting) { update.disabled = true; reg.waiting.postMessage('TPF_ACTIVATE_UPDATE'); } });
    sw.register('sw.js', {updateViaCache:'none'}).then(registration => {
      reg = registration; reveal(); refresh();
      reg.addEventListener('updatefound', () => {
        const worker = reg.installing;
        if (worker) worker.addEventListener('statechange', () => { if (worker.state === 'installed') reveal(); });
      });
      document.addEventListener('visibilitychange', () => { if (!document.hidden && navigator.onLine) reg.update().catch(() => {}); });
    }).catch(() => { setState('오프라인 준비 실패 · 일반 웹사이트로 이용할 수 있습니다.'); });
  }
  refresh();
})();
