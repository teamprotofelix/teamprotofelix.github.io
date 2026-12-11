'use strict';
(() => {
  const install=document.querySelector('#pwa-install'), update=document.querySelector('#pwa-update'), state=document.querySelector('#pwa-state');
  const check=document.querySelector('#pwa-check'), notice=document.querySelector('#pwa-update-top');
  if(!install||!update||!state)return;
  let promptEvent=null, reg=null, checking=false, reloadOnChange=false;
  const standalone=()=>matchMedia('(display-mode: standalone)').matches||navigator.standalone===true;
  const setState=text=>{state.textContent=window.tpfT?.(text)??text;};
  const refresh=()=>{
    install.hidden=standalone()||!promptEvent;
    if(!navigator.onLine)setState('오프라인 · 저장된 HQ 자료만 이용할 수 있습니다.');
    else if(reg?.waiting&&navigator.serviceWorker?.controller)setState('새 버전이 준비되었습니다. 새 버전 적용 버튼을 눌러 주세요.');
    else if(standalone())setState('앱 모드 · 외부 서비스는 인터넷 연결이 필요합니다.');
    else if(navigator.serviceWorker?.controller)setState('HQ 오프라인 준비 완료 · 외부 서비스 제외');
    else setState('온라인 · 오프라인 저장은 브라우저 지원 및 최초 준비 완료 후 가능합니다.');
  };
  window.addEventListener('beforeinstallprompt',event=>{event.preventDefault();promptEvent=event;refresh();});
  window.addEventListener('appinstalled',()=>{promptEvent=null;refresh();});
  install.addEventListener('click',async()=>{if(!promptEvent)return;const pending=promptEvent;promptEvent=null;install.hidden=true;try{await pending.prompt();await pending.userChoice;}catch{}refresh();});
  if('serviceWorker' in navigator&&window.isSecureContext){
    const sw=navigator.serviceWorker;
    const reveal=()=>{const ready=!!(reg?.waiting&&sw.controller);update.hidden=!ready;if(notice)notice.hidden=!ready;if(check)check.hidden=!reg;refresh();};
    const observe=worker=>{if(!worker)return;worker.addEventListener('statechange',()=>{if(worker.state==='installed'||worker.state==='redundant')reveal();});};
    const checkUpdate=async(manual=false)=>{
      if(!reg||checking)return;
      if(!navigator.onLine){if(manual)setState('인터넷 연결 후 업데이트를 확인하세요.');return;}
      if(reg.waiting){reveal();return;}
      checking=true;if(check)check.disabled=true;if(manual)setState('새 버전 확인 중…');
      try{await reg.update();observe(reg.installing);reveal();if(manual&&!reg.waiting)setState(reg.installing?'새 버전 준비 중 · 완료 후 적용 버튼이 나타납니다.':'업데이트 확인 요청 완료 · 새 버전이 발견되면 안내합니다.');}
      catch{if(manual)setState('업데이트 확인 실패 · 연결 상태를 확인한 뒤 다시 시도하세요.');}
      finally{checking=false;if(check)check.disabled=false;}
    };
    reloadOnChange=!!sw.controller;
    sw.addEventListener('controllerchange',()=>{reveal();if(reloadOnChange){location.reload();return;}reloadOnChange=!!sw.controller;});
    update.addEventListener('click',()=>{if(reg?.waiting){update.disabled=true;reg.waiting.postMessage('TPF_ACTIVATE_UPDATE');}});
    if(check)check.addEventListener('click',()=>checkUpdate(true));
    sw.register('sw.js',{updateViaCache:'none'}).then(registration=>{
      reg=registration;reg.addEventListener('updatefound',()=>observe(reg.installing));observe(reg.installing);reveal();checkUpdate();
      document.addEventListener('visibilitychange',()=>{if(!document.hidden)checkUpdate();});
      window.addEventListener('online',()=>{reveal();checkUpdate();});
    }).catch(()=>setState('오프라인 준비 실패 · 일반 웹사이트로 이용할 수 있습니다.'));
  }
  window.addEventListener('online',refresh);window.addEventListener('offline',refresh);refresh();
})();
